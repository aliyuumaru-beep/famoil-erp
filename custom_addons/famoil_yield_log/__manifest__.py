{
    'name': 'FamOil Batch Yield Log',
    'version': '17.0.1.0.0',
    'category': 'Manufacturing',
    'summary': 'Records actual per-batch input/output quantities for yield variance analysis',
    'author': 'FamOil FTZ',
    'depends': ['mrp', 'uom'],
    'data': [
        'security/ir.model.access.csv',
        'data/sequences.xml',
        'views/famoil_batch_yield_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
